import os
import re
from typing import List, Dict, Any, Optional
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

class ReActAgent:
    """
    A Resilient ReAct Agent that implements Reasoning + Acting.
    Designed for robustness, the agent uses a Thought -> Action -> Observation cycle.
    Includes a 'Reflection' step for self-correction when tools fail.
    """
    
    SYSTEM_PROMPT = """You are a highly capable and resilient AI Research Agent.
You solve complex queries by breaking them down into steps using the ReAct (Reasoning + Acting) framework.

FORMAT:
Thought: Describe your reasoning and what you need to find out.
Action: choose one tool to use (e.g., search: "query")
Observation: [The tool's output will appear here]
... (Repeat Thought/Action/Observation if needed)
Answer: Provide the final answer to the original query.

TOOLS:
- search: A web search tool to find real-time information. Usage: search: "query"

RULES:
1. Always start with a 'Thought:'.
2. Only perform ONE action at a time.
3. Stop generating after you output an 'Action:'. The system will provide the 'Observation:'.
4. If a search result is empty or irrelevant, you MUST 'Reflect' on why it failed and try a different query.
5. Provide a concise but comprehensive 'Answer:'.

EXAMPLE:
Query: Who is the current CEO of Microsoft?
Thought: I need to find the current CEO of Microsoft. I will search for the latest information.
Action: search: "current CEO of Microsoft 2024"
Observation: Satya Nadella is the CEO of Microsoft since 2014...
Answer: Satya Nadella is the current CEO of Microsoft.
"""

    def __init__(self, model=None, base_url=None):
        # Load from env if not provided
        self.model = model or os.getenv("MODEL_NAME", "gpt-4o-mini")
        self.base_url = base_url or os.getenv("BASE_URL", None)
        
        # Initialize OpenAI client (Ollama is compatible with OpenAI API)
        self.client = OpenAI(
            api_key=os.getenv("OPENAI_API_KEY", "ollama"), # Ollama doesn't need a real key but OpenAI lib requires one
            base_url=self.base_url
        )
        self.tools = {}
        self.max_iterations = 5

    def add_tool(self, tool_map: Dict[str, Any]):
        self.tools.update(tool_map)

    def _extract_action(self, text: str) -> Optional[tuple]:
        """Extract tool name and input from the LLM output."""
        match = re.search(r"Action:\s*(\w+):\s*\"(.*?)\"", text)
        if match:
            return match.group(1), match.group(2)
        return None

    def run(self, query: str):
        print(f"\n[QUERY] {query}")
        messages = [
            {"role": "system", "content": self.SYSTEM_PROMPT},
            {"role": "user", "content": query}
        ]
        
        iteration = 0
        while iteration < self.max_iterations:
            iteration += 1
            print(f"--- Iteration {iteration} ---")
            
            # 1. Call LLM with stop sequence
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                stop=["Observation:"],
                temperature=0
            )
            
            content = response.choices[0].message.content.strip()
            print(content)
            
            # Check for Answer
            if "Answer:" in content:
                return content.split("Answer:")[-1].strip()
            
            # 2. Extract Action
            action_info = self._extract_action(content)
            if not action_info:
                # If no action and no answer, the model might be hallucinating or stuck
                messages.append({"role": "assistant", "content": content})
                messages.append({"role": "user", "content": "Notice: You did not provide an Action or an Answer. Please continue using the ReAct format."})
                continue
                
            tool_name, tool_input = action_info
            
            # 3. Execute Tool
            if tool_name in self.tools:
                observation = self.tools[tool_name](tool_input)
                
                # Check for "No results" to trigger reflection
                if "No results found" in observation:
                    observation = f"{observation}\nReflection: The previous search failed. I need to rethink my search query or try a different approach."
                
                print(f"Observation: {observation}")
                
                # Update messages
                messages.append({"role": "assistant", "content": content})
                messages.append({"role": "user", "content": f"Observation: {observation}"})
            else:
                error_msg = f"Observation: Error - Tool '{tool_name}' not found."
                messages.append({"role": "assistant", "content": content})
                messages.append({"role": "user", "content": error_msg})
                
        return "Failed to find an answer within the iteration limit."

if __name__ == "__main__":
    # Quick test if run directly
    from tools import get_tools
    agent = ReActAgent()
    agent.add_tool(get_tools())
    print(agent.run("What is the population of Tokyo in 2024?"))
