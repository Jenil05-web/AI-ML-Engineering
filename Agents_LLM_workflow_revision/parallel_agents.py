from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from dotenv import load_dotenv

from langchain.agents import create_agent
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
import time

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

class AgentState(TypedDict):
    math_task: str
    research_task: str
    math_result: str
    research_result: str
    final_answer: str

def math_node(state:AgentState):
    print("Math Agent Started")

    result = math_agent.invoke({
        "messages":[
            {"role":"user", "content": state["math_task"]}
        ]
    })

    return {
        "math_result":result["messages"][-1].content
    }

def research_node(state:AgentState):
    print("Research Agent Started")

    result = research_agent.invoke({
        "messages":[
            {"role":"user", "content":state["research_task"] }
        ]
    })

    return {
        "research_result":result["messages"][-1].content
    }

def generate_answer(state: AgentState):

    response = llm.invoke(f"""
    Combine the following worker agent results
    into a clear final answer.

    Mathematical result:
    {state["math_result"]}

    Research result:
    {state["research_result"]}

    Do not invent missing information.
    """)

    return {"final_answer": response.content}

builder = StateGraph(AgentState)

builder.add_node("math", math_node)
builder.add_node("research", research_node)
builder.add_node("generate_answer", generate_answer)

builder.add_edge(START, "math")
builder.add_edge(START, "research")

builder.add_edge(
    ["math", "research"],
    "generate_answer"
)

builder.add_edge("generate_answer", END)

graph = builder.compile()

start_time = time.perf_counter()

result = graph.invoke({
    "math_task": "Multiply 25 and 8.",
    "research_task": "Explain what RAG is."
})

print(result["final_answer"])

print("Execution time:", time.perf_counter() - start_time)