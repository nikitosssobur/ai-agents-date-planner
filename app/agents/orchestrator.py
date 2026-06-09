import anthropic
from pydantic import BaseModel
from typing import List, Callable, Dict, Any
from app.agents.agent import AIAgentRouter
from app.prompts import ORCHESTRATOR_SYSTEM




class AIOrchestrator:
    """Analogue of the main app (FastAPI() instance) application"""

    def __init__(self, client: anthropic.Anthropic, model: str = "claude-sonnet-4-5"):
        self.client = client
        self.model = model
        self.sub_agents: Dict[str, AIAgentRouter] = {}
        self.tools_schemas = []

    def include_agent(self, agent: AIAgentRouter):
        """Connecting a subagent to the main orchestrator (as app.include_router in FastAPI)"""
        self.sub_agents[agent.name] = agent
        print(f"Subagent [{agent.name}] has successfully connected to the orchestrator.")
        sub_agent_tool = {
            "name": f"call_sub_agent_{agent.name}",
            "description": f"Invoke the specialized sub-agent '{agent.name}'. System role: {agent.system_prompt[:100]}...",
            "input_schema": {
                "type": "object",
                "properties": {
                    "sub_agent_prompt": {
                        "type": "string",
                        "description": "The specific instruction or context to pass to this sub-agent."
                    }
                },
                "required": ["sub_agent_prompt"]
            }
        }
        self.tools_schemas.append(sub_agent_tool)


    def run_agent(self, agent_name: str, user_prompt: str) -> str:
        """Launching a specific router (agent) in its isolated cycle"""
        agent = self.sub_agents.get(agent_name)
        if not agent:
            raise ValueError(f"Agent {agent_name} is not found.")

        messages = [{"role": "user", "content": user_prompt}]

        # Standard processing cycle (Reasoning Loop) for the selected agent
        for _ in range(5):  # 5-step limit
            kwargs = {
                "model": agent.model,
                "max_tokens": 1500,
                "system": agent.system_prompt,
                "messages": messages
            }
            if agent.tools_schemas and len(agent.tools_schemas) > 0:
                kwargs["tools"] = agent.tools_schemas

            response = self.client.messages.create(**kwargs)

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


    def run_pipeline(self, main_user_prompt: str) -> str:
        """ORCHESTRATOR MAIN LOOP (Called top-level model)"""
        #The orchestrator's system prompt is passed here.
        system_prompt = ORCHESTRATOR_SYSTEM

        messages = [{"role": "user", "content": main_user_prompt}]

        print("\n The main AI Orchestrator (Sonnet) has taken control...")

        final_agent_called = False
        # Global coordinator cycle (maximum 10 steps for the entire chain)
        for turn in range(10):
            response = self.client.messages.create(
                model=self.model,  # Calling the MAIN orchestrator model (Sonnet)
                max_tokens=4000,
                system=system_prompt,
                tools=self.tools_schemas,
                messages=messages
            )

            messages.append({"role": "assistant", "content": response.content})

            # If the orchestrator has collected all the data from the subagents and is ready to issue a final response
            if response.stop_reason == "end_turn":
                if final_agent_called:
                    print("The orchestrator completed the coordination and generated the final report.")
                    return str(response.content[0].text)
                else:
                    print("The orchestrator attempted to terminate the job early. Returning it to the pipeline...")
                    messages.append({
                        "role": "user",
                        "content": "You have not completed the entire chain. You MUST proceed and invoke the remaining sub-agents until the streaming availability is verified."
                    })
                    continue


            # If the orchestrator decides to call some sub-agent
            elif response.stop_reason == "tool_use":
                for block in response.content:
                    if block.type == "tool_use":
                        tool_name = block.name
                        tool_input = block.input
                        tool_id = block.id

                        # Extract the subagent name from the tool name (call_sub_agent_xxx)
                        agent_name = tool_name.replace("call_sub_agent_", "")
                        sub_prompt = str(tool_input.get("sub_agent_prompt", ""))

                        if agent_name == "streaming_checker":
                            final_agent_called = True

                        print(f"The orchestrator delegates the task to the subagent [{agent_name}]...")

                        # We launch the subagent and receive JSON/text from it
                        sub_agent_result = self.run_agent(agent_name, sub_prompt)

                        # We return the result of the subagent's work back to the Orchestrator!
                        messages.append({
                            "role": "user",
                            "content": [{"type": "tool_result", "tool_use_id": tool_id, "content": sub_agent_result}]
                        })

        return "Orchestrator global turn limit exceeded."