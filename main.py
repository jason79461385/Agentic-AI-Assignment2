import os
from agent import ReActAgent
from tools import get_tools
from dotenv import load_dotenv

load_dotenv()

def run_benchmarks():
    """Execute the three tasks specified in the assignment PDF."""
    
    agent = ReActAgent()
    agent.add_tool(get_tools())
    
    tasks = [
        "What fraction of Japan's population is Taiwan's population as of 2025? (Show your calculation steps)",
        "Compare the main display specs of iPhone 15 and Samsung S24 (specifically looking for refresh rates and peak brightness).",
        "Who is the CEO of the startup 'Morphic' AI search? (If you find conflicting results or no results, reflect and try again.)"
    ]
    
    results = {}
    
    for i, query in enumerate(tasks, 1):
        print("="*50)
        print(f"BENCHMARK TASK {i}: {query}")
        print("="*50)
        try:
            answer = agent.run(query)
            results[f"Task {i}"] = answer
            print("\n" + "#"*30)
            print(f"FINAL ANSWER {i}: {answer}")
            print("#"*30 + "\n")
        except Exception as e:
            print(f"Error executing Task {i}: {e}")
            results[f"Task {i}"] = f"Error: {e}"
            
    return results

if __name__ == "__main__":
    if not os.getenv("OPENAI_API_KEY"):
        print("[!] CRITICAL ERROR: OPENAI_API_KEY is not set. Most agents are dead on arrival without a brain. Set it in .env.")
    else:
        run_benchmarks()
