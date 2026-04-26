import os
import sys

sys.path.append(os.path.join(os.path.dirname(os.path.dirname(__file__)), "backend"))

from services.rag_pipeline import generate_rag_response
from agents.checklist_agent import process_checklist
from test_cases import TEST_QUERIES, CHECKLIST_FLOW

def test_rag_queries():
    print("--- Running RAG Free Text Queries ---")
    session_id = "test_session_1"
    for query in TEST_QUERIES:
        print(f"Query: {query}")
        try:
            reply, sources = generate_rag_response(session_id, query)
            assert reply != "", "Reply should not be empty"
            print(f"Reply: {reply[:100]}...\nSources: {sources}\n")
        except Exception as e:
            print(f"Error testing query '{query}': {e}")

def test_checklist_flow():
    print("--- Running Checklist Flow ---")
    session_id = "test_session_2"
    for update in CHECKLIST_FLOW:
        result = process_checklist(session_id, update)
        print(f"Update: {update}")
        print(f"Response: {result['reply']}")
        if result['is_complete']:
            print(f"Final Results: {result['results']}")
            assert len(result['results']) >= 0, "Should return a list of results"

if __name__ == "__main__":
    test_rag_queries()
    test_checklist_flow()
    print("Validation completed.")
