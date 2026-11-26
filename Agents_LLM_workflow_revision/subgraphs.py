# A Subgraph is a graph inside another graph.
# In LangGraph, we can divide a large workflow into smaller, independent workflows and then connect them to create a larger application.

from typing import TypedDict
from langgraph.graph import StateGraph, START , END

# Child Graph State

class ResearchState(TypedDict):
    topic :str
    research:str

# Child Graph Node

def research_topic(state : ResearchState):
    return {
        "research":f"Research findings about {state['topic']}"
    }

# Build child graph

research_builder = StateGraph(ResearchState)
research_builder.add_node("research", research_topic)
research_builder.add_edge(START, "research")
research_builder.add_edge("research" , END)

research_graph = research_builder.compile()

# ---- Child graph created ---- #

# ---- Parent Graph ---- #

# parent graph state
class BlogState(TypedDict):
    topic :str
    research : str

blog_builder = StateGraph(BlogState)
""" Previously, we added normal Python functions as nodes.
Now we're adding an entire compiled graph as a node!"""

# Add child graph as a node
blog_builder.add_node("research_subgraph", research_graph)

# Define Workflow
blog_builder.add_edge(START , "research_subgraph")
blog_builder.add_edge("research_subgraph", END) 

# Compile parent graph
blog_graph = blog_builder.compile()

# Execute parent graph

result = blog_graph.invoke({
    "topic": "Artificial Intelligence"
})

print(result)

