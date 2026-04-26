import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), "backend"))

from services.rag_pipeline import generate_rag_response
from config import settings

settings.GROQ_API_KEY = "dummy_key"

try:
    generate_rag_response("test1", "Give me colleges in tamil nadu")
except Exception as e:
    import traceback
    traceback.print_exc()
