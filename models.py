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

# Location models
class LocationCreate(BaseModel):
    """Request to create a location"""
    label: str
    address_line1: str
    address_line2: Optional[str] = None
    landmark: Optional[str] = None
    city: str
    state: str
    pincode: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    phone_number: Optional[str] = None
    delivery_instructions: Optional[str] = None
    is_default: bool = False

class LocationUpdate(BaseModel):
    """Request to update a location"""
    label: Optional[str] = None
    address_line1: Optional[str] = None
    address_line2: Optional[str] = None
    landmark: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    pincode: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    phone_number: Optional[str] = None
    delivery_instructions: Optional[str] = None
    is_default: Optional[bool] = None

class LocationResponse(BaseModel):
    """Location response"""
    id: str
    user_id: str
    label: str
    address_line1: str
    address_line2: Optional[str]
    landmark: Optional[str]
    city: str
    state: str
    pincode: str
    latitude: Optional[float]
    longitude: Optional[float]
    is_default: bool
    is_verified: bool
    phone_number: Optional[str]
    delivery_instructions: Optional[str]
    created_at: str
    last_used_at: str

# Search with user context
class SearchRequestWithUser(BaseModel):
    """Search request with user and location info"""
    list_text: str
    user_id: Optional[str] = None  # If authenticated
    location_id: Optional[str] = None