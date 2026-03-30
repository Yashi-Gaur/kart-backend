from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os

from models import SearchRequest, SearchResponse, ParsedItem
from services.ai_parser import AIParser

# Load environment variables from .env
load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="Kart Backend",
    description="AI-powered shopping search backend",
    version="0.1.0"
)

# CORS middleware: allows your iOS app to call this backend
# In production, replace "*" with your actual iOS app domain
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # TODO: restrict this in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize AI parser (singleton pattern)
ai_parser = AIParser()

@app.get("/")
async def root():
    """Health check endpoint"""
    return {"status": "ok", "message": "Kart Backend v0.1"}

@app.post("/api/search", response_model=SearchResponse)
async def search_items(request: SearchRequest):
    """
    Main search endpoint.
    
    Receives: {"list_text": "potatoes, PS5, bean bag"}
    Returns: {"items": [...], "raw_input": "..."}
    
    Flow:
    1. Receive raw shopping list from iOS app
    2. Send to Claude API for parsing
    3. Return structured items
    
    Later (Phase 1 continuation):
    4. Take parsed items → search SerpAPI/Amazon/Flipkart in parallel
    5. Rank results
    6. Return top products with prices/images
    """
    
    if not request.list_text.strip():
        raise HTTPException(status_code=400, detail="list_text cannot be empty")
    
    try:
        # Parse the shopping list using Claude
        parsed_data = await ai_parser.parse_shopping_list(request.list_text)
        
        # Convert to Pydantic models (validates structure)
        items = [ParsedItem(**item) for item in parsed_data]
        
        # Return response
        return SearchResponse(
            items=items,
            raw_input=request.list_text
        )
        
    except ValueError as e:
        # Invalid input or AI parsing failed
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        # Unexpected error
        print(f"Unexpected error: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

if __name__ == "__main__":
    import uvicorn
    host = os.getenv("BACKEND_HOST", "0.0.0.0")
    port = int(os.getenv("BACKEND_PORT", 8000))
    
    print(f"Starting Kart Backend on http://{host}:{port}")
    print(f"API docs available at http://{host}:{port}/docs")
    
    uvicorn.run(app, host=host, port=port)