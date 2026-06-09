import anthropic
from pydantic import BaseModel
from typing import List, Callable, Dict, Any
from app.agents.agent import AIAgentRouter





class AIOrchestrator:
    """Analogue of the main app (FastAPI() instance) application"""

    def __init__(self, client: anthropic.Anthropic, model: str = "claude-3-5-sonnet-20241022"):
        self.client = client
        self.model = model
        self.sub_agents: Dict[str, AIAgentRouter] = {}


    def include_agent(self, agent: AIAgentRouter):
        """Connecting a subagent to the main orchestrator (as app.include_router in FastAPI)"""
        self.sub_agents[agent.name] = agent
        print(f"Subagent [{agent.name}] has successfully connected to the orchestrator.")


    def run_agent(self, agent_name: str, user_prompt: str) -> str:
        """Launching a specific router (agent) in its isolated cycle"""
        agent = self.sub_agents.get(agent_name)
        if not agent:
            raise ValueError(f"Agent {agent_name} is not found.")

        messages = [{"role": "user", "content": user_prompt}]

        # Standard processing cycle (Reasoning Loop) for the selected agent
        for _ in range(5):  # 5-step limit
            response = self.client.messages.create(
                model=agent.model,
                max_tokens=1500,
                system=agent.system_prompt,
                tools=agent.tools_schemas if agent.tools_schemas else None,
                messages=messages
            )

            messages.append({"role": "assistant", "content": response.content})

            if response.stop_reason == "end_turn":
                return response.content[0].text

            elif response.stop_reason == "tool_use":
                for block in response.content:
                    if block.type == "tool_use":
                        tool_name = block.name
                        tool_input = block.input
                        tool_id = block.id

                        # We call a function linked to the agent
                        handler = agent.tools_mapping.get(tool_name)
                        if handler:
                            print(
                                f"   [Tool Execution] Subagent '{agent_name}' calls '{tool_name}' with parameters: {tool_input}")
                            result = handler(**tool_input)
                            messages.append({
                                "role": "user",
                                "content": [{"type": "tool_result", "tool_use_id": tool_id, "content": str(result)}]
                            })
        return "The number of steps has been exceeded."