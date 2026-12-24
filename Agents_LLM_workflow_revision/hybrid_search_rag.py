import re
from dotenv import load_dotenv
from langchain_core.documents import Document
from langchain_community.retrievers import BM25Retriever
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma

load_dotenv()

documents = [
    Document(
        page_content="ERR-429 indicates that the API rate limit has been exceeded.",
        metadata={"doc_id": "doc1"}
    ),
    Document(
        page_content="Exponential backoff helps recover from temporary API failures.",
        metadata={"doc_id": "doc2"}
    ),
    Document(
        page_content="LiteLLM provides routing between multiple model providers.",
        metadata={"doc_id": "doc3"}
    ),
    Document(
        page_content="Fallback models improve application reliability when a provider fails.",
        metadata={"doc_id": "doc4"}
    ),
    Document(
        page_content="LangGraph is a framework for building stateful agent workflows.",
        metadata={"doc_id": "doc5"}
    )
]

# Create BM25 retriever:
def tokenize(text:str):
    return re.findall(r"\w+", text.lower())

bm25_retriever = BM25Retriever.from_documents(
    documents,
    preprocess_func=tokenize, # preprocess_func specifies how the text is converted into tokens before BM25 processes it.
    k=3
)

# Create the semantic retriever :

embeddings = OpenAIEmbeddings(
    model="text-embedding-3-small"
)

vector_store = Chroma.from_documents(
    documents = documents,
    embedding = embeddings
)

semantic_retriever = vector_store.as_retriever(
    search_kwargs={"k": 3}
)

query = "How can I recover from ERR-429?"

bm25_results = bm25_retriever.invoke(query)
semantic_results = semantic_retriever.invoke(query)

print("BM25 Results:")

for doc in bm25_results:
    print(doc.metadata["doc_id"], doc.page_content)

print("\nSemantic Search Results:")

for doc in semantic_results:
    print(doc.metadata["doc_id"], doc.page_content)

    """How do we combine both results?
We can use an algorithm called Reciprocal Rank Fusion (RRF).

Rather than directly adding BM25 scores and semantic similarity scores, RRF combines documents based on their positions in the two ranked lists"""

def reciprocal_rank_fusion(result_lists, c=60):

    scores = {}
    unique_docs = {}

    for results in result_lists:

        for rank, doc in enumerate(results, start=1):

            doc_id = doc.metadata["doc_id"]

            unique_docs[doc_id] = doc

            scores[doc_id] = (
                scores.get(doc_id, 0)
                + 1 / (c + rank)
            )

    ranked_ids = sorted(
        scores,
        key=scores.get,
        reverse=True
    )

    return [unique_docs[doc_id] for doc_id in ranked_ids]

hybrid_results = reciprocal_rank_fusion([
    bm25_results,
    semantic_results
])

print("\nHybrid Search Results:")

for doc in hybrid_results[:3]:
    print(doc.metadata["doc_id"], doc.page_content)
