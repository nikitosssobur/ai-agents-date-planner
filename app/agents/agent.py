import anthropic
from pydantic import BaseModel
from typing import List, Callable, Dict, Any


class AIAgentRouter:
    """An analogue of APIRouter from FastAPI for a specific AI subagent"""
    def __init__(self, name: str, system_prompt: str, model: str = "claude-3-5-sonnet-20241022"):
        self.name = name
        self.system_prompt = system_prompt
        self.model = model
        self.tools_schemas: List[Dict[str, Any]] = []
        self.tools_mapping: Dict[str, Callable] = {}


    def register_tool(self, name: str, description: str, pydantic_model: type[BaseModel]):
        """Method for registering a tool (handler) for this agent"""
        def decorator(func: Callable):
            schema = {
                "name": name,
                "description": description,
                "input_schema": pydantic_model.model_json_schema()
            }
            self.tools_schemas.append(schema)
            self.tools_mapping[name] = func
            return func
        return decorator