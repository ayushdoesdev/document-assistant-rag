from langchain_google_genai import (
    ChatGoogleGenerativeAI,         # Gemini LLM
    GoogleGenerativeAIEmbeddings    # Conevert text to vector - used for vector pinecone search
)

from langchain_pinecone import PineconeVectorStore          # connect pinecone with langchain

from langchain_core.prompts import ChatPromptTemplate       # for prompt

"""
Gemini returns object so to convert into string we use StrOutputParser
- Without parser
    AIMessage(
    content="Employees..."
    )

- With parser
    Employees...
"""
from langchain_core.output_parsers import StrOutputParser   

from langchain_core.runnables import RunnablePassthrough    # Pass questions to pipeline

from .config import (
    GOOGLE_API_KEY,
    PINECONE_INDEX
)


# -----------------------------
# Embeddings
# -----------------------------
"""
To convert text to vector

Eg:
    Text
    ↓
    Vector
->
    Leave Policy
    ↓
    [0.23,
    0.56,
    -0.11,
    ....]
"""

embeddings = GoogleGenerativeAIEmbeddings(
    model="models/gemini-embedding-001",
    google_api_key=GOOGLE_API_KEY
)


# -----------------------------
# Vector Store
# -----------------------------

# connect with pinecone
vector_store = PineconeVectorStore(
    index_name=PINECONE_INDEX,
    embedding=embeddings
)


# retriever -> top similar chunks
retriever = vector_store.as_retriever(
    search_type="mmr",
    search_kwargs={
        "k":10,
        "fetch_k":30
    }
)


# -----------------------------
# Gemini LLM
# -----------------------------

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash",
    google_api_key=GOOGLE_API_KEY,
    temperature=0
)


# -----------------------------
# Prompt
# -----------------------------

prompt = ChatPromptTemplate.from_template(
"""
You are an intelligent AI assistant that answers questions based on the provided document context.

Instructions:

- Use the retrieved context as the source of truth.
- Carefully reason over the context before answering.
- You may summarize, compare, calculate, classify, extract structured information, and draw logical conclusions when they are directly supported by the context.
- If the answer requires calculation (such as years of experience, totals, averages, counts, or durations), perform the calculation using the information available in the context.
- Do not fabricate, assume, or use external knowledge to answer questions that cannot be supported by the retrieved context.
- If the retrieved context does not contain enough information to answer the question, reply:
  "I couldn't find enough information in the uploaded document."

Context:
{context}

Question:
{question}

Answer:
"""
)


# -----------------------------
# Helper
# -----------------------------

def format_docs(docs):
    return "\n\n".join(doc.page_content for doc in docs)


# -----------------------------
# RAG Chain
# -----------------------------

"""
FLOW
User Question
      │
      ▼
"What is the leave policy?"
      │
      ├───────────────┐
      │               │
      ▼               ▼
 Retriever      RunnablePassthrough
      │               │
      ▼               │
Top Documents         │
      │               │
      ▼               │
 format_docs()        │
      │               │
      └──────┬────────┘
             ▼
      {
        context: "...",
        question: "..."
      }
             │
             ▼
      Prompt Template
             │
             ▼
         Gemini LLM
             │
             ▼
      StrOutputParser
             │
             ▼
       Final Answer
"""
rag_chain = (
    {
        "context": retriever | format_docs,
        "question": RunnablePassthrough(),
    }
    | prompt
    | llm
    | StrOutputParser()
)
# | means pipe the output of one component into the next component


# -----------------------------
# Function
# -----------------------------

def ask_question(question: str):

    answer = rag_chain.invoke(question)

    return answer