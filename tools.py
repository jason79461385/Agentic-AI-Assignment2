import os
import time
from typing import Dict, Any, List
from tavily import TavilyClient
from duckduckgo_search import DDGS
from googlesearch import search
from dotenv import load_dotenv

load_dotenv()

class SearchTool:
    def __init__(self):
        self.tavily_key = os.getenv("TAVILY_API_KEY")
        if self.tavily_key:
            self.tavily = TavilyClient(api_key=self.tavily_key)
        else:
            self.tavily = None

    def execute(self, query: str) -> str:
        print(f"[*] Searching for: {query}")
        
        # 1. Tavily
        if self.tavily:
            try:
                response = self.tavily.search(query=query, search_depth="advanced", max_results=3)
                results = response.get("results", [])
                if results:
                    return "\n---\n".join([f"Source: {r['url']}\nContent: {r['content']}" for r in results])
            except Exception as e:
                print(f"[!] Tavily failed: {e}")

        # 2. Google Search (New syntax)
        print("[*] Trying Google Search...")
        try:
            results = []
            # In googlesearch-python 1.3.0, search() returns a generator.
            # We just take the first few items.
            for i, url in enumerate(search(query)):
                if i >= 3:
                    break
                results.append(url)
            
            if results:
                return "Top search results found:\n" + "\n".join(results) + "\nReflection: I found these URLs. I should use these specific topics to refine my next search or try to answer based on general knowledge if these support it."
        except Exception as e:
            print(f"[!] Google Search failed: {e}")

        # 3. DuckDuckGo (Retry with correct syntax)
        print("[*] Trying DuckDuckGo...")
        try:
            from duckduckgo_search import DDGS
            with DDGS() as ddgs:
                results = list(ddgs.text(query, max_results=3))
            if results:
                return "\n---\n".join([f"Source: {r['href']}\nContent: {r['body']}" for r in results])
        except Exception as e:
            print(f"[!] DuckDuckGo failed: {e}")
            
        return "No results found. Reflection: Public search is currently unstable. I will provide an answer based on my internal knowledge or ask for a more specific query."

def get_tools():
    """Returns a dictionary of available tools."""
    search_tool = SearchTool()
    return {
        "search": search_tool.execute
    }
