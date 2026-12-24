from typing import TypedDict, Literal

from dotenv import load_dotenv
from pydantic import BaseModel, Field
from langchain.agents import create_agent
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, START, END

load_dotenv()

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)


# 1. Define worker tools
@tool
def multiply(a: int, b: int) -> int:
    """Multiply two integers."""
    return a * b


@tool
def search_knowledge_base(topic: str) -> str:
    """Retrieve information about RAG, LangGraph, or AI agents."""
    knowledge = {
        "rag": "RAG combines retrieval with text generation.",
        "langgraph": "LangGraph is used to build stateful AI workflows.",
        "agents": "AI agents use language models and tools to accomplish tasks.",
    }
    return knowledge.get(topic.strip().lower(), "Information not available.")


# 2. Create specialized worker agents
math_agent = create_agent(
    model=llm,
    tools=[multiply],
    system_prompt="You are a math assistant. Use the multiplication tool.",
)

research_agent = create_agent(
    model=llm,
    tools=[search_knowledge_base],
    system_prompt=(
        "You are an AI engineering research assistant. "
        "Use the knowledge base tool with a topic key, and do not invent facts."
    ),
)


# 3. Define shared state and structured routing
class AgentState(TypedDict):
    question: str
    next_agent: str
    task: str
    results: list[str]
    final_answer: str


class SupervisorDecision(BaseModel):
    next_agent: Literal["math", "research", "finish"]
    task: str = Field(
        description="Task to delegate, or an empty string if finished"
    )


supervisor_llm = llm.with_structured_output(SupervisorDecision)


# 4. Supervisor and worker nodes
def supervisor_node(state: AgentState):
    decision = supervisor_llm.invoke(f"""
    You are a supervisor managing two worker agents.

    Available agents:
    - math: Multiplies two integers.
    - research: Retrieves AI engineering information.

    User question:
    {state["question"]}

    Results collected so far:
    {state["results"]}

    Select the next worker and assign a specific task.
    Do not repeat completed tasks.
    Select finish when all required tasks are completed,
    or if no available worker can handle the remaining task.
    """)

    print("Supervisor selected:", decision.next_agent)

    return {
        "next_agent": decision.next_agent,
        "task": decision.task,
    }


def math_node(state: AgentState):
    response = math_agent.invoke({
        "messages": [
            {"role": "user", "content": state["task"]}
        ]
    })
    answer = response["messages"][-1].content
    return {"results": state["results"] + [f"Math: {answer}"]}


def research_node(state: AgentState):
    response = research_agent.invoke({
        "messages": [
            {"role": "user", "content": state["task"]}
        ]
    })
    answer = response["messages"][-1].content
    return {"results": state["results"] + [f"Research: {answer}"]}


def route_agent(state: AgentState):
    return state["next_agent"]


def generate_answer(state: AgentState):
    response = llm.invoke(f"""
    Answer the user's question using the collected worker results.
    Do not invent missing results. If a task remained unanswered,
    clearly explain the limitation.

    Question:
    {state["question"]}

    Results:
    {state["results"]}
    """)
    return {"final_answer": response.content}


# 5. Build the supervisor graph
builder = StateGraph(AgentState)

builder.add_node("supervisor", supervisor_node)
builder.add_node("math", math_node)
builder.add_node("research", research_node)
builder.add_node("finish", generate_answer)

builder.add_edge(START, "supervisor")
builder.add_conditional_edges(
    "supervisor",
    route_agent,
    {
        "math": "math",
        "research": "research",
        "finish": "finish",
    },
)

builder.add_edge("math", "supervisor")
builder.add_edge("research", "supervisor")
builder.add_edge("finish", END)

graph = builder.compile()


# 6. Run the workflow
if __name__ == "__main__":
    result = graph.invoke(
        {
            "question": "Multiply 25 and 8 and explain what RAG is.",
            "next_agent": "",
            "task": "",
            "results": [],
            "final_answer": "",
        },
        config={"recursion_limit": 20},
    )

    print("\nFinal Answer:")
    print(result["final_answer"])
