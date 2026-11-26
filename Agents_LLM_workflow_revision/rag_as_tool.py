from dotenv import load_dotenv
from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma
from langchain_core.tools import tool
from langchain_text_splitters import RecursiveCharacterTextSplitter

load_dotenv()

# 1. Create sample documents
documents = [
    Document(
        page_content="LangChain is a framework for developing applications powered by language models."
    ),
    Document(
        page_content="LangGraph is used to build stateful, multi-step AI agent workflows."
    ),
    Document(
        page_content="RAG combines information retrieval with language generation to answer questions using external knowledge."
    ),
    Document(
        page_content="OpenAI provides embedding models that convert text into numerical vectors."
    )
]

# Split document into chunks

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=100,
    chunk_overlap=20
)
chunks = text_splitter.split_documents(documents)

# Create Embeddings

embeddings = OpenAIEmbeddings(
    model = "text-embedding-3-small"
)

# Store embeddings in chroma

vector_store = Chroma.from_documents(
    documents=chunks,
    embeddings = embeddings,
    collection_name="rag-agent-demo"
)


# Create Retriever

retriever = vector_store.as_retriever(
    search_kwargs={"k": 2}
)

"""This creates a retriever from the vector store.
- k=2 means retrieve the two most relevant chunks.
- retriever.invoke(query) performs the similarity search.
- The result is a list of Document objects."""


# Convert the retriever into a tool so that a agent can use it laterwards
@tool
def search_knowledge_base(query:str)-> str:
    """Search the knowledge base for information related to user's question"""
    results = retriever.invoke(query)

    return "\n\n".join(
        [doc.page_content for doc in results]
    )

# Test the Tool
response = search_knowledge_base.invoke({
    "query":" What is Langgraph used for ?"
})

print (response)

