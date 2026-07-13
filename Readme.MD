# Project Structure

## Demo

### Demo Home Page

![Demo Home Page](./home-page.png)

```text
rag-fastapi-pinecone/
│
├── app/
│   ├── config.py
│   ├── ingest.py
│   ├── rag.py
│   ├── api.py
│   └── main.py
│
├── requirements.txt
├── .env
├── Dockerfile
└── README.md
```

# 🚀 Running the RAG Application

## Prerequisites
Make sure you've completed the ingestion step:
```bash
./.venv/bin/python app/ingest.py
```

## Installation
Install the new dependencies:
```bash
./.venv/bin/pip install -r requirements.txt
```

## Running the Application

### 1. Start the FastAPI Backend
In terminal 1:
```bash
./.venv/bin/uvicorn app.api:app --reload --port 8000
```

The API will be available at:
- **API**: http://localhost:8000
- **Docs**: http://localhost:8000/docs (interactive API documentation)

### 2. Start the Streamlit Frontend
In terminal 2:
```bash
./.venv/bin/streamlit run app/frontend.py
```

The frontend will open at: http://localhost:8501

## Architecture

```
┌─────────────────┐
│    Streamlit    │ (User Interface)
│   Frontend      │
└────────┬────────┘
         │ HTTP
         ▼
┌─────────────────┐
│     FastAPI     │ (REST API)
│   Backend       │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│    RAG Chain    │ (Question Answering)
│  (rag.py)       │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│    Pinecone     │ (Vector Store)
│   + Gemini      │ (LLM)
└─────────────────┘
```

## API Endpoints

### POST /ask
Ask a question about the employee handbook

**Request:**
```json
{
  "question": "What is the leave policy?"
}
```

**Response:**
```json
{
  "question": "What is the leave policy?",
  "answer": "Based on the employee handbook..."
}
```

### GET /health
Health check endpoint

### GET /docs
Interactive API documentation (Swagger UI)

## Troubleshooting

- **Cannot connect to API**: Make sure the FastAPI backend is running on port 8000
- **Quota exceeded error**: Your Google API quota may be exhausted. Wait a bit and try again
- **No answer found**: The document might not contain the information. Try rephrasing your question
