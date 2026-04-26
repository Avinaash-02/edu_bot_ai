from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from routes.chat_routes import router as chat_router
from routes.checklist_routes import router as checklist_router

app = FastAPI(title="College Admission Chatbot API")

# Enable CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(chat_router, prefix="/api", tags=["Chat"])
app.include_router(checklist_router, prefix="/api", tags=["Checklist"])

@app.get("/")
def root():
    return {"message": "College Admission Chatbot Backend is running."}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
