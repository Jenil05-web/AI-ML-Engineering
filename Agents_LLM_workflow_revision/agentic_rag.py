from typing import TypedDict, Annotated

from dotenv import load_dotenv

from langchain_core.documents import Document
from langchain_core.tools import tool
from langchain_core.messages import HumanMessage,  SystemMessage

from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_chroma import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter

from langgraph.graph import StateGraph, START
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition

load_dotenv()

# 1. Create knowledge base
documents = [
    Document(page_content="LangChain is a framework for developing applications powered by language models."),
    Document(page_content="LangGraph is used to build stateful, multi-step AI agent workflows."),
    Document(page_content="RAG combines information retrieval with language generation to answer questions using external knowledge."),
    Document(page_content="OpenAI provides embedding models that convert text into numerical vectors.")
]


splitter = RecursiveCharacterTextSplitter(chunk_size = 100, chunk_overlap = 20)

chunks = splitter.split_documents(documents)

embeddings = OpenAIEmbeddings(
    model = "text-embedding-3-small"
)

vector_store = Chroma.from_documents(
    documents=chunks,
    embedding=embeddings,
    collection_name="rag_agent_demo"
)

retriever = vector_store.as_retriever(
    search_kwargs = {"k": 2}
)

# Create retriever Tool 

@tool
def search_knowledge_base(query:str)-> str:
    "Search from the knowledge base about the user question"

    results = retriever.invoke(query)

    return "\n\n".join(
        [doc.page_content for doc in results]
    )

tools = [search_knowledge_base]

# Create LLM

llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0
).bind_tools(tools)

# Define Agent state

class AgentState(TypedDict):
    messages : Annotated[list, add_messages]

# LLM node

def call_model(state : AgentState):
    system_prompt = SystemMessage(
        content = """
        You are a helpful RAG assistant.

        Use the search_knowledge_base tool when you need
        information from the knowledge base.

        Answer using the retrieved information.
        If the knowledge base does not contain the answer,
        clearly say that the information is unavailable.
        """
    )
    messages = [system_prompt] + state["messages"]
    response = llm.invoke(messages)

    return {"messages":[response]}

# Build Langgraph 

builder = StateGraph(AgentState)
builder.add_node("llm", call_model)
builder.add_node("tools", ToolNode(tools))

builder.add_edge(START , "llm")

builder.add_conditional_edges("llm", tools_condition)


builder.add_egde("tools", "llm")

graph = builder.compile()

# Invoke Agent

result = graph.invoke({
    "messages": [
        HumanMessage(
            content="What is LangGraph used for?"
        )
    ]
})

print(result["messages"][-1].content)


