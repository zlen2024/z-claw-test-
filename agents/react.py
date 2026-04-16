import json
import os
from typing import List, Dict, Any, Callable
from zhipuai import ZhipuAI
from utils.logger import log_event, logger

client = ZhipuAI(api_key=os.getenv("ZHIPUAI_API_KEY", "mock_key"))

class ReActAgent:
    def __init__(self, model_name: str, system_prompt: str, tools: List[Dict[str, Any]] = None, tool_funcs: Dict[str, Callable] = None):
        self.model_name = model_name
        self.system_prompt = system_prompt
        self.tools = tools or []
        self.tool_funcs = tool_funcs or {}
        self.messages = [{"role": "system", "content": self.system_prompt}]

    def run(self, user_input: str) -> str:
        self.messages.append({"role": "user", "content": user_input})
        log_event("agent_input", {"input": user_input, "model": self.model_name})

        while True:
            # Prepare arguments for the API call
            kwargs = {
                "model": self.model_name,
                "messages": self.messages,
            }
            if self.tools:
                kwargs["tools"] = self.tools

            try:
                response = client.chat.completions.create(**kwargs)
            except Exception as e:
                logger.error(f"Error calling ZhipuAI API: {e}")
                log_event("api_error", {"error": str(e)})
                return f"Error: {e}"

            message = response.choices[0].message

            # Append the model's message to history
            if message.tool_calls:
                # Add the assistant message with tool calls
                self.messages.append(message.model_dump())

                for tool_call in message.tool_calls:
                    function_name = tool_call.function.name
                    function_args = json.loads(tool_call.function.arguments)

                    log_event("tool_call", {"function": function_name, "arguments": function_args})

                    if function_name in self.tool_funcs:
                        try:
                            # Execute the local function
                            func_result = self.tool_funcs[function_name](**function_args)
                            result_str = json.dumps(func_result)
                            log_event("tool_result", {"function": function_name, "result": func_result})
                        except Exception as e:
                            result_str = json.dumps({"error": str(e)})
                            log_event("tool_error", {"function": function_name, "error": str(e)})
                    else:
                        result_str = json.dumps({"error": f"Tool {function_name} not found"})

                    # Append the tool result to history
                    self.messages.append({
                        "role": "tool",
                        "content": result_str,
                        "tool_call_id": tool_call.id
                    })
                # Loop continues to send the tool result back to the model
            else:
                # The model has produced a final response
                self.messages.append({"role": "assistant", "content": message.content})
                log_event("agent_output", {"output": message.content, "model": self.model_name})
                return message.content
