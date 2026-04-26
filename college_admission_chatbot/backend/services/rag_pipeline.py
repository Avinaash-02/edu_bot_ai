from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from services.retrieval_service import retrieve_top_k
from services.memory_service import get_chat_history, add_chat_message
from config import settings
import json

# Setup the Groq LLM
def get_llm():
    if not settings.GROQ_API_KEY:
        raise ValueError("GROQ_API_KEY is missing. Please set it in your environment variables.")
    return ChatGroq(
        temperature=0.0, # 0.0 to reduce hallucinations
        model_name=settings.GROQ_MODEL,
        groq_api_key=settings.GROQ_API_KEY
    )

def generate_rag_response(session_id: str, query: str):
    """
    Executes the RAG pipeline:
    1. Retrieve relevant college data using Cosine Similarity via ChromaDB.
    2. Format the context.
    3. Construct a prompt with memory and context.
    4. Generate a response strictly based on the context.
    """
    # 1. Retrieve
    top_docs = retrieve_top_k(query, k=5)
    
    if not top_docs:
        return "I couldn't find matching colleges in the dataset. Please refine your query.", []
        
    context_str = "\n\n".join([doc.page_content for doc in top_docs])
    source_colleges = [doc.metadata.get("college_name", "Unknown") for doc in top_docs]
    
    # 2. Prompt Template enforcing NO HALLUCINATION
    system_prompt = """You are a STRICT AI College Admission Assistant using RAG.
    Your task is to answer the user's query based ONLY on the provided college data context.
    
    <context>
    {context}
    </context>
    
    ⚠️ CRITICAL RULES:
    1. Answer ONLY from retrieved dataset.
    2. DO NOT hallucinate.
    3. If no data found, say "No colleges found based on your criteria".
    4. ALWAYS return structured output EXACTLY in the format below.
    
    🎯 OUTPUT FORMAT (STRICT):
    
    ----------------------------------------
    🏫 College Name: <name>

    📍 Location:
    City: <city>
    State: <state>

    🎓 Course Details:
    Stream: <stream>
    Department: <department>
    Entrance Exam: <exam>

    📊 Eligibility:
    Minimum % Required: <percentage>
    Reservation: <category>
    Rank Range: <rank>

    🏨 Facilities:
    Hostel: <yes/no>

    📄 Required Documents:
    - <doc1>
    - <doc2>

    📅 Application Timeline:
    Start Date: <start_date>
    End Date: <end_date>

    💼 Placements:
    Top Recruiters:
    - <company1>
    - <company2>
    ----------------------------------------

    🎯 SUMMARY:
    - Best colleges based on marks
    - Colleges with strong placements
    - Upcoming deadlines
    """
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        MessagesPlaceholder(variable_name="chat_history"),
        ("human", "{input}")
    ])
    
    llm = get_llm()
    chain = prompt | llm
    
    # Get history
    history = get_chat_history(session_id)
    
    # Generate
    response = chain.invoke({
        "context": context_str,
        "chat_history": history,
        "input": query
    })
    
    # Save memory
    add_chat_message(session_id, "user", query)
    add_chat_message(session_id, "ai", response.content)
    
    return response.content, source_colleges
