from dotenv import load_dotenv
load_dotenv()  # Must run before any imports that read env vars at module level

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import os
from services.search_engine import SearchEngine
from models import SearchResponseWithProducts, ItemWithProducts, Product

from models import SearchRequest, SearchResponse, ParsedItem
from services.ai_parser import AIParser

from routers import auth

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

app.include_router(auth.router)

# Initialize AI parser (singleton pattern)
ai_parser = AIParser()

@app.get("/")
async def root():
    """Health check endpoint"""
    return {"status": "ok", "message": "Kart Backend v0.1"}

@app.post("/api/search", response_model=SearchResponseWithProducts)
async def search_items(request: SearchRequest):
    """
    Main search endpoint with product results.
    
    Flow:
    1. Parse shopping list with AI
    2. Search each item on SerpAPI (Google Shopping)
    3. Rank and return products with prices, images, ratings
    """
    
    if not request.list_text.strip():
        raise HTTPException(status_code=400, detail="list_text cannot be empty")
    
    try:
        # Step 1: Parse the shopping list using AI/mock parser
        print(f"📝 Parsing: {request.list_text}")
        parsed_data = await ai_parser.parse_shopping_list(request.list_text)
        items = [ParsedItem(**item) for item in parsed_data]
        
        # Step 2: Search for products
        search_engine = SearchEngine()
        items_with_products = await search_engine.search_items(
            [item.dict() for item in items]
        )
        
        # Step 3: Convert to response format
        results = []
        for item_data in items_with_products:
            results.append(ItemWithProducts(
                item=ParsedItem(**item_data["item"]),
                products=[Product(**p) for p in item_data["products"]]
            ))
        
        return SearchResponseWithProducts(
            items=results,
            raw_input=request.list_text
        )
        
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        print(f"Unexpected error: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

if __name__ == "__main__":
    import uvicorn
    host = os.getenv("BACKEND_HOST", "0.0.0.0")
    port = int(os.getenv("BACKEND_PORT", 8000))
    
    print(f"Starting Kart Backend on http://{host}:{port}")
    print(f"API docs available at http://{host}:{port}/docs")
    
    uvicorn.run(app, host=host, port=port)