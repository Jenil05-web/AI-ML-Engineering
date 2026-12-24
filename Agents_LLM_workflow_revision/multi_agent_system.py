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

@tool
def call_math_agent(query:str)-> str:
    """Delegate mathematical calculations to a Math Agent"""
    print("Delegating to Math Agent")

    result = math_agent.invoke({
        "messages":[
            {"role": "user", "content": query}
        ]
    })

    return result["messages"][-1].content

@tool
def call_research_agent(query:str)->str:
    """Delegate AI engineering research to the Research Agent."""
    print("Delegating to Research Agent...")

    result = research_agent.invoke({
        "messages":[
            {"role":"user", "content":query}
        ]
    })

    return result["messages"][-1].content


supervisor_agent = create_agent(
    model = llm,
    tools=[
        call_math_agent,
        call_research_agent
    ],
    system_prompt="""
You are a supervisor responsible for managing specialized agents.

    Your responsibilities:
    1. Understand the user's request.
    2. Delegate mathematical tasks to the Math Agent.
    3. Delegate research tasks to the Research Agent.
    4. Delegate multiple tasks when necessary.
    5. Combine the results into a clear final answer.

    Do not perform specialized tasks yourself when a relevant worker is available."""
)

result = supervisor_agent.invoke({
    "messages": [
        {
            "role": "user",
            "content": "Multiply 25 and 8, and explain what RAG is."
        }
    ]
})


""" First we created tools then we created agents using create_agent()

But now we wanted our supervisor to communicate with math_agent.

The problem is that math_agent is a runnable agent, not a tool definition that we can directly expose in the supervisor's tools list.

So we created a wrapper function.

@tool
def call_math_agent(query: str) -> str:
    result = math_agent.invoke({
        "messages": [
            {"role": "user", "content": query}
        ]
    })
    return result["messages"][-1].content


"""





