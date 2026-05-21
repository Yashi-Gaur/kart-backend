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
    
class Product(BaseModel):
    """Single product result from search"""
    name: str
    price: float
    currency: str
    image_url: str
    product_url: str
    rating: float
    reviews_count: int
    platform: str
    seller: str
    delivery_info: str
    in_stock: bool
    score: Optional[float] = None

class ItemWithProducts(BaseModel):
    """Parsed item with its product search results"""
    item: ParsedItem
    products: List[Product]

class SearchResponseWithProducts(BaseModel):
    """Response with both parsed items and product results"""
    items: List[ItemWithProducts]
    raw_input: str