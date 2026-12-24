# Sequential Workflow : 
"A linear, step-by-step pipeline where tasks execute in a strict, predefined order. The output of one step directly serves as the input for the next."

In sequential workflows, execution follows a fixed path.

# Parallel Workflow :
"pattern where multiple independent tasks or sub-agents execute simultaneously, and their outputs are later aggregated or merged."

In parallel workflows, multiple branches execute together.

# Conditional Workflow
"How it Works: If condition X is met, go to Module A; else if condition Y is met, go to Module B."

In conditional workflows, the next step is selected based on a condition or decision.

-> Uses add_conditional_edges() for dynamic routing.

# Tool Calling :
Tool calling allows an LLM to request the execution of external functions or tools when it needs additional capabilities.

@tool: Converts a Python function into a LangChain tool.

bind_tools(): Makes tools available to the LLM.

# 4. LangGraph Fundamentals

State: Stores information shared across workflow nodes.

Node: A function that performs a specific task and returns state updates.

Edge: Defines the connection and execution flow between nodes.

Reducer: Defines how state updates are combined with existing state.

StateGraph: Used to construct workflows.

START and END: Represent workflow entry and exit points.

TypedDict defines the structure of agent state.

Annotated[list, add_messages] defines a message list with an append/update reducer.

state["messages"] provides access to conversation history.

Nodes return state updates using dictionaries

# Memory in AI Agents :

Short Term Memory - remembers message within an conversation
Long Term Memory - Retains information across different conversations

 # "Short Term Memory :"

memory = InMemorySaver() , it is used in langgraph for managing the memory of chats in conversation.

config = {
    "configurable": {
        "thread_id": "user_1"
    }
}
 Unique thread ID is given to map the conversation later on

# "Long Term Memory : "

InMemoryStore() -> used for long term memory in langgraph.

# Human in the Loop :
 interrupt() — pauses the workflow and asks for human input.
 Execute → Interrupt → Human decision → Resume → Continue.

# Structured Outputs — get predictable, validated responses from LLMs.
response in a predictable format so our Python application can use individual values.
We'll use Pydantic with LangChain's with_structured_output()
Enums, Literal Types and Validation
1. The problem we're solving
Suppose we ask an LLM to classify a customer query.

We want the output category to be one of:
- Billing
- Technical
- General
But the LLM might return "Payment Issue", "Technical Support" or "Other".

Our application may expect only the three predefined categories.

We need to enforce the allowed values.

for this purpose we use "Literal"

# Subgraphs :
 A Subgraph is a graph inside another graph.
 In LangGraph, we can divide a large workflow into smaller, independent workflows and then connect them to create a larger application.

 # RAG with Agents - (Agentic RAG)
 ![alt text](image.png)

 Traditional RAG: predefined retrieval pipeline.
Agentic RAG: LLM makes decisions about retrieval and other available tools.

Hybrid Search : -> Semantic search + Keyword search. (Meaning based search technique + Word based search technique)
BM25 is a keyword-based document ranking algorithm.

Reciprocal Rank fusion technique (RRF) is used to combine both the results of Semantic search and BM25 search
![alt text](image-6.png)

ReRanking :
Hybrid Search improves our ability to retrieve relevant documents, but it doesn't guarantee that the most useful documents appear at the top.
![alt text](image-8.png)
A reranker takes the initially retrieved documents, evaluates their relevance to the user's question more closely, and reorders them.

Bi encoder and cross encoder : 
![alt text](image-7.png)

# LLM GateWay :
An LLM Gateway provides a unified access layer for interacting with multiple LLM providers, MCPs 
Instead of heavily coupling our application to one provider, we can use a common interface to access different models.
LiteLLM is an Opensource SDK which is used for making LLMGateways (https://www.litellm.ai/)

And if we want to bind our LLM gateway with existing Langgraph architecture then the only change which we have to make is that
in the  rag_agent.py file , change only this : 
import os

llm = ChatOpenAI(
    model="primary_model",
    base_url="http://127.0.0.1:4000/v1",
    api_key=os.environ["LITELLM_MASTER_KEY"],
    temperature=0,
    max_retries=0
).bind_tools(tools)

![alt text](image-1.png)
![alt text](image-2.png)

# FastMCP :

It is an Opensource library which helps us to instantly make MCPs for our server 
It can convert any tool and host it as a MCP
(https://gofastmcp.com/docs/getting-started/quickstart)

# Multi Agent Systems : 
A multi-agent system consists of multiple AI agents that work together to accomplish a larger task.
![alt text](image-3.png)

LangChain provides "create_agent()" as a higher-level interface that handles the standard model and tool execution loop for us. It is built on LangGraph 
Supervisor agent is used for coordinating the multiple agents
A supervisor is an agent responsible for coordinating other specialized agents
![alt text](image-4.png)

Parallel Agent Execution : 
![alt text](image-5.png)

Agent Handoffs :
One agent can transfer control to another agent instead of always returning control to a supervisor.

RAG Evaluation : 





