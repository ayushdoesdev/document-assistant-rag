import streamlit as st
import requests
import json
from pathlib import Path

# Page config
st.set_page_config(
    page_title="Employee Handbook RAG",
    page_icon="📖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Sidebar
st.sidebar.title("⚙️ Settings")
api_url = st.sidebar.text_input(
    "API URL",
    value="http://localhost:8000",
    help="Base URL of the FastAPI backend"
)

st.sidebar.markdown("---")

# Document Upload Section
st.sidebar.title("📤 Upload Documents")
st.sidebar.markdown("Upload PDF documents to expand your knowledge base")

uploaded_file = st.sidebar.file_uploader(
    "Choose a PDF file",
    type="pdf",
    help="Upload a PDF document to add to the knowledge base"
)

if uploaded_file is not None:
    if st.sidebar.button("📥 Upload & Index", use_container_width=True):
        with st.sidebar.spinner("📝 Processing document..."):
            try:
                files = {"file": (uploaded_file.name, uploaded_file.read(), "application/pdf")}
                response = requests.post(
                    f"{api_url}/upload",
                    files=files,
                    timeout=120
                )
                
                if response.status_code == 200:
                    result = response.json()
                    st.sidebar.success(f"✅ {result['message']}", icon="✅")
                    st.sidebar.info(f"Document: {result['filename']}")
                else:
                    error_detail = response.json().get('detail', 'Unknown error')
                    st.sidebar.error(f"❌ Error: {error_detail}", icon="❌")
            except requests.exceptions.Timeout:
                st.sidebar.error("⏱️ Request timed out. Large files may take longer.", icon="⏱️")
            except requests.exceptions.ConnectionError:
                st.sidebar.error(f"❌ Cannot connect to API at {api_url}", icon="❌")
            except Exception as e:
                st.sidebar.error(f"❌ Error: {str(e)}", icon="❌")

st.sidebar.markdown("---")
st.sidebar.markdown("""
### About
This application uses **Retrieval Augmented Generation (RAG)** 
to answer questions about uploaded documents.

The system:
1. 📤 Accepts PDF documents
2. 🔄 Splits & embeds documents
3. 📍 Stores in vector database
4. 🤖 Uses Gemini AI to generate answers
5. ✅ Grounds answers in your documents
""")

# Main content
st.title("📖 Document Assistant")
st.markdown("Upload documents and ask questions about them instantly!")

# Health check
try:
    health_response = requests.get(f"{api_url}/health", timeout=2)
    if health_response.status_code == 200:
        col1, col2 = st.columns([1, 3])
        with col1:
            st.success("✅ API Connected", icon="✅")
except Exception as e:
    st.error(f"❌ Cannot reach API at {api_url}", icon="❌")
    st.info("Make sure the FastAPI backend is running: `uvicorn app.api:app --reload`")

st.markdown("---")

# Question input
col1, col2 = st.columns([4, 1])
with col1:
    user_question = st.text_input(
        "Ask a question:",
        placeholder="e.g., What is the leave policy?",
        label_visibility="collapsed"
    )

with col2:
    submit_button = st.button("🔍 Ask", use_container_width=True)

# Process question
if submit_button and user_question:
    if not user_question.strip():
        st.warning("Please enter a question")
    else:
        with st.spinner("🤔 Thinking..."):
            try:
                response = requests.post(
                    f"{api_url}/ask",
                    json={"question": user_question},
                    timeout=30
                )
                
                if response.status_code == 200:
                    result = response.json()
                    
                    # Display answer
                    st.markdown("### 💡 Answer")
                    st.markdown(result["answer"])
                    
                    # Add feedback
                    st.markdown("---")
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        if st.button("👍 Helpful"):
                            st.success("Thank you for the feedback!")
                    with col2:
                        if st.button("👎 Not helpful"):
                            st.info("We'll work on improving this")
                    with col3:
                        if st.button("🔄 Ask another"):
                            st.rerun()
                
                elif response.status_code == 400:
                    st.error("Invalid question. Please try again.")
                else:
                    st.error(f"Error: {response.json().get('detail', 'Unknown error')}")
                    
            except requests.exceptions.Timeout:
                st.error("Request timed out. Please try again.")
            except requests.exceptions.ConnectionError:
                st.error(f"Cannot connect to API at {api_url}")
                st.info("Make sure the FastAPI backend is running")
            except Exception as e:
                st.error(f"An error occurred: {str(e)}")

# Example questions
st.markdown("---")
st.markdown("### 📝 Example Questions")
example_questions = [
    "What is the leave policy?",
    "How many vacation days do employees get?",
    "What are the benefits?",
    "How do I request time off?"
]

cols = st.columns(2)
for i, question in enumerate(example_questions):
    with cols[i % 2]:
        if st.button(f"❓ {question}", key=f"example_{i}"):
            user_question = question
            with st.spinner("🤔 Thinking..."):
                try:
                    response = requests.post(
                        f"{api_url}/ask",
                        json={"question": question},
                        timeout=30
                    )
                    if response.status_code == 200:
                        result = response.json()
                        st.markdown("### 💡 Answer")
                        st.markdown(result["answer"])
                except Exception as e:
                    st.error(f"Error: {str(e)}")

