from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langchain_core.messages import ToolMessage
import os
import requests
from langchain_core.messages import HumanMessage, ToolMessage

@tool
def google_search(query: str, num_results: int = 5) -> str:
    api_key = os.getenv("SERPAPI_API_KEY")
    if not api_key:
        return "Search error: SERPAPI_API_KEY is not set."

    try:
        resp = requests.get(
            "https://serpapi.com/search",
            params={
                "engine": "google",
                "q": query,
                "num": num_results,
                "api_key": api_key,
            },
            timeout=10,
        )
        resp.raise_for_status()
        data = resp.json()
    except requests.RequestException as exc:
        return f"Search error: {exc}"

    results = data.get("organic_results", [])[:num_results]
    if not results:
        return f"No results found for: {query}"

    lines = [
        f"{i + 1}. {item.get('title', 'No title')} — {item.get('link', '')}\n   {item.get('snippet', '')}"
        for i, item in enumerate(results)
    ]
    return "\n".join(lines)

"""SerpApi is a commercial scraping API that turns live search engine results pages  
like Google Search, Google Maps, YouTube, and Bing—into clean, structured JSON."""
"""https://serpapi.com/"""


llm = ChatOpenAI(
    model = "gpt-4o-mini",
    temperature= 0
)
llm_with_tools = llm.bind_tools([google_search])
response = llm_with_tools.invoke(
    "Where is the pyramid of Giza located ?"
)
print(response.tool_calls)

tools = [google_search]

tool_map = {t.name: t for t in tools}

messages = [HumanMessage(content="Where is the pyramid of Giza located?")]

MAX_STEPS = 5
for _ in range(MAX_STEPS):
    ai_msg = llm_with_tools.invoke(messages)
    messages.append(ai_msg)

    if not ai_msg.tool_calls:
        print("Final answer:\n", ai_msg.content)
        break

    for call in ai_msg.tool_calls:
        selected_tool = tool_map.get(call["name"])
        if selected_tool is None:
            result = f"Tool error: unknown tool '{call['name']}'."
        else:
            result = selected_tool.invoke(call["args"])

        messages.append(
            ToolMessage(content=str(result), tool_call_id=call["id"])
        )
else:
    print("Stopped: reached max tool-calling steps.")   

