from pydantic import BaseModel
from typing import List, Optional

class SearchRequest(BaseModel):
    """Request model: raw shopping list from user"""
    list_text: str  # e.g., "potatoes, PS5, bean bag"

class ParsedItem(BaseModel):
    """Single parsed item with category info"""
    name: str                    # "potatoes"
    category: str                # "grocery"
    quantity: int                # 2
    unit: Optional[str] = None   # "kg"
    platforms: List[str]         # ["blinkit", "zepto", "instamart"]

class SearchResponse(BaseModel):
    """Response model: parsed structured items"""
    items: List[ParsedItem]
    raw_input: str