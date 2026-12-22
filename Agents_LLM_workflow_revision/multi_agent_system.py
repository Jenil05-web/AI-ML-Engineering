from dotenv import load_dotenv

from langchain.agents import create_agent
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI

load_dotenv()


llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0
)


# 1. Define tools
@tool
def multiply(a: int, b: int) -> int:
    """Multiply two integers."""
    return a * b


@tool
def search_knowledge_base(topic: str) -> str:
    """Retrieve information about an AI engineering topic."""

    knowledge = {
        "rag": "RAG combines retrieval with text generation.",
        "langgraph": "LangGraph is used to build stateful AI workflows.",
        "agents": "AI agents use language models and tools to accomplish tasks."
    }

    return knowledge.get(
        topic.lower(),
        "Information not available."
    )


# 2. Create Math Agent
math_agent = create_agent(
    model=llm,
    tools=[multiply],
    system_prompt="""
    You are a mathematical assistant.
    Use the available tool to perform multiplication.
    Provide accurate calculation results.
    """
)


# 3. Create Research Agent
research_agent = create_agent(
    model=llm,
    tools=[search_knowledge_base],
    system_prompt="""
    You are an AI engineering research assistant.
    Retrieve information from the knowledge base.
    Do not invent unavailable information.
    """
)


# 4. Execute Math Agent
math_result = math_agent.invoke({
    "messages": [
        {"role": "user", "content": "Multiply 25 and 8."}
    ]
})

print("Math Agent:", math_result["messages"][-1].content)


# 5. Execute Research Agent
research_result = research_agent.invoke({
    "messages": [
        {"role": "user", "content": "Explain what RAG is."}
    ]
})

print("Research Agent:", research_result["messages"][-1].content)
