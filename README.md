# College Admission Chatbot

An end-to-end AI-powered College Admission Assistant leveraging RAG (Retrieval-Augmented Generation).

## Features
- **Ask Any Question Mode:** Free chat powered by LangChain and Groq API using ChromaDB for RAG.
- **Guided Checklist Mode:** A structured conversational flow to securely and accurately filter colleges based on explicit user requirements.
- **Session Memory:** Remembers user context and checklist state across the session.
- **Strictly No Hallucination:** Answers are bounded explicitly by the provided dataset.

## Architecture

User -> Frontend (HTML/CSS/JS)
  |
  v
FastAPI Backend -> Router (Endpoints)
  |
  +--> Free Chat (College Agent) -> RAG Pipeline -> Groq LLM
  |                                   ^
  |                                   | (Cosine Similarity)
  |                                   v
  +--> Guided Checklist (Checklist) -> ChromaDB (Vector DB)
                                      ^
                                      |
                                  Embeddings (HuggingFace)

## RAG Pipeline Explained
1. **Chunking**: We read the `colleges.csv` and convert each row into a rich textual `Document` (chunk). This preserves semantic associations between a college's name, its criteria, and locations.
2. **Embeddings**: We use `sentence-transformers/all-MiniLM-L6-v2` locally (via HuggingFaceEmbeddings) to transform these text chunks into dense vectors.
3. **ChromaDB**: Vectors are stored in a ChromaDB instance.
4. **Cosine Similarity**: When a query arrives, it is embedded. ChromaDB compares the query vector to the document vectors using Cosine Similarity to retrieve the top K most mathematically aligned chunks.
5. **Generation**: The retrieved chunks are formatted into a rigid system prompt. The Groq LLM answers the query strictly utilizing only that contextual window, eliminating hallucinations.

## Setup Instructions

1. **Install Dependencies**
   It's recommended to create a virtual environment:
   ```bash
   pip install fastapi uvicorn pandas langchain langchain-community langchain-groq langchain-huggingface sentence-transformers chromadb pydantic pydantic-settings
   ```

2. **Environment Variables**
   Create a `.env` file in the root or export the following variable in your terminal:
   ```bash
   set GROQ_API_KEY=your_actual_groq_api_key
   ```

3. **Data Ingestion (Run once)**
   Run the ingestion script to create the ChromaDB instance:
   ```bash
   cd data_ingest
   python ingest.py
   ```

4. **Run Backend**
   Start the FastAPI server:
   ```bash
   cd backend
   python main.py
   ```
   The API will be available at `http://localhost:8000`.

5. **Run Frontend**
   Simply open `frontend/index.html` in your web browser. No local web server is strictly required since it uses vanilla JS and calls the absolute backend URL, but running it via Live Server is recommended.

6. **Testing**
   To validate the pipeline without the UI:
   ```bash
   cd test_validation
   python validator.py
   ```
