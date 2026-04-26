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
   **Documentation**
====================================================================
               COLLEGE ADMISSION CHATBOT DOCUMENTATION
====================================================================

This document serves as the complete guide to running the College Admission Chatbot, along with a detailed explanation of its architecture, implementation, and features.

====================================================================
                    PART 1: STEP-BY-STEP EXECUTION
====================================================================

Follow these exact steps to run the complete end-to-end project.

STEP 1: SETUP YOUR ENVIRONMENT
--------------------------------
1. Open a terminal (Command Prompt or PowerShell) and navigate to the project folder:
   cd d:\ai_college_chatbot\college_admission_chatbot

2. Create a virtual environment (optional but recommended):
   python -m venv venv
   .\venv\Scripts\activate

3. Install all required dependencies:
   pip install -r requirements.txt

STEP 2: CONFIGURE THE API KEY
--------------------------------
1. The chatbot uses the Groq API for generating responses. You must set your API key as an environment variable.
   
   In Windows Command Prompt:
   set GROQ_API_KEY=your_actual_groq_api_key_here
   
   In Windows PowerShell:
   $env:GROQ_API_KEY="your_actual_groq_api_key_here"

STEP 3: RUN DATA INGESTION
--------------------------------
1. We must process the colleges.csv file and embed it into ChromaDB before chatting.
2. Run the ingestion script:
   cd data_ingest
   python ingest.py

3. Wait for it to print "Data ingestion complete!". This creates a local `chroma_db` folder containing the vector database.

STEP 4: START THE BACKEND SERVER
--------------------------------
1. Navigate back to the root and then into the backend folder:
   cd ..\backend

2. Start the FastAPI server:
   python main.py

3. You should see "Uvicorn running on http://0.0.0.0:8000". Leave this terminal window open and running.

STEP 5: RUN THE FRONTEND UI
--------------------------------
1. Open your File Explorer.
2. Navigate to `d:\ai_college_chatbot\college_admission_chatbot\frontend`.
3. Double-click the `index.html` file. It will open in your default web browser.
4. You can now use the Chatbot! Click on "Ask Anything" for RAG queries or "Guided Checklist" to filter colleges based on strict preferences.

STEP 6: RUN TESTS (OPTIONAL)
--------------------------------
1. Open a new terminal window.
2. Navigate to the testing folder:
   cd d:\ai_college_chatbot\college_admission_chatbot\test_validation
3. Run the validation script:
   python validator.py


====================================================================
             PART 2: ARCHITECTURE & IMPLEMENTATION DETAILS
====================================================================

Goal Description
-----------------
Build an end-to-end College Admission Chatbot leveraging RAG (Retrieval-Augmented Generation) with ChromaDB, LangChain, and Groq API. The system supports two modes:
1. Ask Any Question Mode: Free chat using RAG over the college dataset.
2. Guided Checklist Mode: A structured conversational flow to collect user preferences and filter colleges accordingly.

The backend is powered by FastAPI, and the frontend uses plain HTML/CSS/JS. Session memory tracks user preferences and conversation history.

Architecture & Flow
--------------------
User -> Frontend (HTML/JS)
  |
  v
API Requests -> FastAPI Backend -> Router
  |
  +--> Free Text Query -> College Agent -> RAG Pipeline
  |                                          v
  |                                      Embed Query (HuggingFace) -> ChromaDB
  |                                          v
  |                                      Retrieve Context -> Groq LLM -> Response
  |
  +--> Checklist Flow -> Checklist Agent -> Data Filter/Retriever -> Results

RAG and Embeddings Explanation
-------------------------------
- Chunking: The college dataset is split into smaller, meaningful pieces (one row per college mapped to a rich text description). This preserves semantic meaning without overwhelming the LLM's context limit.
- Embeddings: Each chunk is converted into a high-dimensional vector using HuggingFace's `sentence-transformers/all-MiniLM-L6-v2`. These vectors capture the semantic essence of the text.
- Cosine Similarity: A mathematical metric used to measure how similar two vectors are. We use this to find the most relevant college information matching a user's question.
- RAG Pipeline: When a user asks a question, we embed the question, use cosine similarity to find the top-5 most relevant chunks from ChromaDB, and feed those chunks to the LLM (Groq) as context. The LLM generates an answer strictly based on that context.


====================================================================
                PART 3: CORE FUNCTIONALITIES BUILT
====================================================================

1. Ask Any Question Mode (RAG)
   - Utilizes `all-MiniLM-L6-v2` locally for fast, reliable embeddings without external API costs.
   - When a user asks a question, the top 5 most relevant college chunks are retrieved using Cosine Similarity.
   - The context is passed to the Groq LLM (`llama-3.1-8b-instant`) with a strict prompt enforcing ZERO hallucination: 
     "DO NOT hallucinate or make up any information. If the answer is not in the context, say 'No data available'."

2. Guided Checklist Mode
   - The `Checklist Agent` asks the user a sequence of questions (Name, State, Branch, Percentage, Category).
   - Once all questions are answered, the backend strictly filters the dataset (`colleges.csv`) to match those criteria exactly.
   - It guarantees no hallucination because it returns structured data straight from the file based on pure filtering logic, bypassing the LLM entirely for deterministic accuracy.

3. Session Memory
   - The frontend generates a unique `Session ID` on load.
   - The backend `memory_service.py` uses this ID to store both the chat history (for context in free chat) and the checklist state.

4. Premium Frontend
   - Custom vanilla HTML/CSS/JS with a sleek dark-mode aesthetic.
   - Includes interactive sidebar, clear visual distinctions between User and AI messages, and smooth bouncing-dot loading animations.
   - Source college tags are elegantly displayed below RAG responses to verify information lineage.
