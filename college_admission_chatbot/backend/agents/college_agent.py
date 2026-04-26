from services.rag_pipeline import generate_rag_response

def handle_college_query(session_id: str, query: str):
    """
    Agent responsible for free-text RAG queries.
    """
    reply, sources = generate_rag_response(session_id, query)
    return reply, sources
